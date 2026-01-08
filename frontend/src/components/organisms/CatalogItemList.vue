<script lang="ts">
import type { components } from '@/types/api/types'
import { defineComponent } from 'vue'
import { useCatalogItemList } from '@/composables/useCatalogItemList'
import { buttonClass } from '@/utils/style'
import FormSelectField from '@/components/molecules/FormSelectField.vue'
import FormInputNumberField from '@/components/molecules/FormInputNumberField.vue'
import FormInputField from '@/components/molecules/FormInputField.vue'
import CatalogItemTableRow from '@/components/molecules/CatalogItemTableRow.vue'
import MediaImg from '@/components/atoms/MediaImg.vue'
import PaginationNav from '@/components/molecules/PaginationNav.vue'
import SortToggleButton from '@/components/atoms/SortToggleButton.vue'

export default defineComponent({
  components: {
    FormSelectField,
    FormInputNumberField,
    FormInputField,
    CatalogItemTableRow,
    MediaImg,
    PaginationNav,
    SortToggleButton,
  },

  setup() {
    const state = useCatalogItemList({ listSelectorId: 'main-list' })
    return {
      ...state,
      buttonClass,
    }
  },
})
</script>

<template>
  <div>
    <div
      class="p-6 bg-white border border-gray-200 rounded-base shadow-2xs dark:bg-gray-800 dark:border-gray-700"
    >
      <h5 class="mb-8 text-xl font-semibold tracking-tight text-gray-600 dark:text-white">
        検索条件
      </h5>
      <div class="space-y-8">
        <div>
          <label class="block mb-2 text-sm font-medium text-gray-900 dark:text-white">
            <span>企画回</span>
          </label>
          <div class="flex items-center space-x-2">
            <FormSelectField
              v-model="planningCode"
              labelText=""
              :is-width-full="false"
              :option-objs="planningSelectOptions"
              :error-text="errors.planningCode"
              @change="validatePlanningCode"
            />
            <button
              class="text-xs font-medium text-primary-600 dark:text-primary-500 hover:underline"
              @click="planningCode = ''"
            >
              クリア
            </button>
          </div>
        </div>
        <div>
          <label class="block mb-2 text-sm font-medium text-gray-900 dark:text-white">
            <span>カタログ</span>
          </label>
          <div class="flex items-center space-x-2">
            <FormSelectField
              v-model="catalogCode"
              labelText=""
              :is-width-full="false"
              :option-objs="catalogSelectOptions"
              :error-text="errors.catalogCode"
              @change="validateCatalogCode"
            />
            <button
              class="text-xs font-medium text-primary-600 dark:text-primary-500 hover:underline"
              @click="catalogCode = ''"
            >
              クリア
            </button>
          </div>
        </div>
        <div>
          <label
            class="block mb-2 text-sm font-medium text-gray-900 dark:text-white"
            :class="{ 'text-danger-700 dark:text-danger-500': errors.slotAreas.length }"
          >
            <span>使用コマ面積</span>
          </label>

          <div
            class="flex flex-col space-y-2 sm:flex-row sm:space-y-0 sm:space-x-4 sm:items-center"
          >
            <div class="flex items-center space-x-1">
              <FormInputNumberField
                v-model="slotAreaMin"
                :is-width-full="false"
                :is-enable-stepper-button="false"
                @blur="validateSlotArea"
              />
              <span>以上</span>
            </div>

            <div class="flex items-center space-x-1">
              <FormInputNumberField
                v-model="slotAreaMax"
                :is-width-full="false"
                :is-enable-stepper-button="false"
                @blur="validateSlotArea"
              />
              <span>以下</span>
            </div>

            <!-- sm以上用 クリアボタン -->
            <button
              class="hidden sm:inline text-xs font-medium text-primary-600 dark:text-primary-500 hover:underline"
              @click="clearSlotAreas"
            >
              クリア
            </button>
          </div>

          <ul
            v-if="errors.slotAreas.length"
            class="mt-2 text-xs text-danger-700 dark:text-danger-500"
          >
            <li
              v-for="(error, index) in errors.slotAreas"
              :key="index"
            >
              {{ error }}
            </li>
          </ul>

          <!-- モバイル用 クリアボタン -->
          <button
            class="mt-2 sm:hidden text-xs font-medium text-primary-600 dark:text-primary-500 hover:underline"
            @click="clearSlotAreas"
          >
            クリア
          </button>
        </div>

        <!-- <FormInputField
          v-model="searchText"
          labelText="商品名"
          :is-width-full="true"
          :is-enable-clear-button="true"
        />
        <hr class="border-t border-gray-200 dark:border-gray-700" /> -->
        <div>
          <FormInputField
            v-model="itemCode"
            labelText="商品コード"
            :is-width-full="true"
            :is-enable-clear-button="true"
            :error-text="errors.itemCode"
            @blur="validateItemCode"
          />
        </div>
        <div>
          <p
            v-if="hasErrors"
            class="mb-4 text-danger-600 dark:text-danger-500"
          >
            エラーがあります。
          </p>
          <div class="space-x-4">
            <button
              :class="buttonClass('primary', 'md')"
              @click="executeSearch"
            >
              <FontAwesomeIcon
                icon="fa-solid fa-magnifying-glass"
                class="w-4 h-4 mr-2 -ml-1"
              />
              検索
            </button>
            <button
              :class="buttonClass('light', 'md')"
              @click="resetAll"
            >
              クリア
            </button>
          </div>
        </div>
      </div>
    </div>

    <div
      class="mt-12 relative overflow-x-auto"
      :id="listSelectorId"
    >
      <table
        v-if="catalogItems.length > 0"
        class="w-full min-w-[980px] text-sm text-left rtl:text-right text-gray-500 dark:text-gray-400"
      >
        <thead
          class="text-xs text-gray-700 uppercase bg-gray-50 dark:bg-gray-700 dark:text-gray-400"
        >
          <tr>
            <th
              scope="col"
              class="px-6 py-3"
            >
              画像
            </th>
            <th
              scope="col"
              class="px-1 text-center align-middle"
            >
              <SortToggleButton
                :sort="sort"
                :order="order"
                value="item_code"
                @changed="changeSort"
              >
                商品コード
              </SortToggleButton>
            </th>
            <th
              scope="col"
              class="px-6 py-3"
            >
              商品名
            </th>
            <th
              scope="col"
              class="px-6 py-3"
            >
              <SortToggleButton
                :sort="sort"
                :order="order"
                value="planning_code"
                @changed="changeSort"
              >
                企画回
              </SortToggleButton>
            </th>
            <th
              scope="col"
              class="px-6 py-3"
            >
              カタログ
            </th>
            <th
              scope="col"
              class="px-6 py-3"
            >
              ページ
            </th>
            <th
              scope="col"
              class="px-6 py-3"
            >
              <SortToggleButton
                :sort="sort"
                :order="order"
                value="slot_area"
                @changed="changeSort"
              >
                コマ数<br />(面積)
              </SortToggleButton>
            </th>
            <th
              scope="col"
              class="px-6 py-3"
            >
              PDF
            </th>
          </tr>
        </thead>
        <tbody>
          <CatalogItemTableRow
            v-for="citem in catalogItems"
            :key="`${citem.planningCatalogPageId}-${citem.planningCatalogItemId}`"
            :catalog-item="citem"
          />
        </tbody>
      </table>
    </div>
    <PaginationNav
      class="mt-8 md:mt-12"
      :page="page"
      :count="count"
      :total="total"
      :pages="totalPages"
      :current-params="currentParams"
      :base-path="basePath"
      :nav-length="5"
      hash="main-list"
      :edge-nav="true"
    />
  </div>
</template>
