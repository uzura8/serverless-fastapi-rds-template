<script lang="ts">
import { defineComponent } from 'vue'
import SignInForm from '@/components/organisms/SignInForm.vue'

export default defineComponent({
  components: {
    SignInForm,
  },

  setup() {},
})
</script>

<template>
  <div
    class="max-w-xl mx-auto rounded-base shadow dark:border md:mt-0 sm:max-w-md xl:p-0 dark:border-gray-700"
  >
    <div class="p-6 space-y-4 sm:px-8 sm:py-12">
      <h1
        class="mb-10 text-xl font-bold leading-tight tracking-tight text-gray-900 dark:text-white"
      >
        {{ $t('common.signIn') }}
      </h1>
      <SignInForm />
    </div>
  </div>
</template>
